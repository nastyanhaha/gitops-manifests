Vagrant.configure("2") do |config|
  config.vm.box = "ubuntu/jammy64"

  config.vm.provider "virtualbox" do |vb|
    vb.name = "GitOps-Lab3"
    vb.memory = 6144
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
