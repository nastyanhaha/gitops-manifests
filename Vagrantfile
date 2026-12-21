Vagrant.configure("2") do |config|
  config.vm.box = "ubuntu/jammy64"

  config.vm.network "private_network", ip: "192.168.56.50"

  config.vm.provider "virtualbox" do |vb|
    vb.name = "GitOps-Lab3"
    vb.memory = 5120
    vb.cpus = 2
  end

  config.vm.provision "shell", inline: <<-SHELL
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y ansible
  SHELL

  config.vm.provision "ansible_local" do |ansible|
    ansible.install = false
    ansible.playbook = "infra/vagrant/setup-env.yml"
    ansible.provisioning_path = "/vagrant"
  end
end